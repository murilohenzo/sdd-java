package br.example.reservation.infrastructure;

import br.example.reservation.core.application.port.inbound.ReserveStock;
import br.example.reservation.core.domain.ReservationRejected;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;

import static br.example.reservation.core.domain.ReservationRejected.Reason.INSUFFICIENT_STOCK;
import static org.assertj.core.api.Assertions.assertThat;
import static org.junit.jupiter.api.Assertions.assertThrows;

class InitialStockConfigurationTest {

    private static final String SKU = "DEMO-1";

    private final ApplicationContextRunner contextRunner = new ApplicationContextRunner()
            .withUserConfiguration(ReservationConfiguration.class);

    @Test
    @DisplayName("estoque-inicial-configuravel/TI-01 — CA-01: sem a propriedade, o saldo inicial é de dez unidades")
    void defaultsToTenUnits() {
        contextRunner.run(context -> {
            assertThat(context).hasNotFailed();
            assertExactStock(context.getBean(ReserveStock.class), 10);
        });
    }

    @ParameterizedTest(name = "reservation.initial-stock={0}")
    @ValueSource(ints = {3, 0})
    @DisplayName("estoque-inicial-configuravel/TI-02 — CA-02: a propriedade define o saldo inicial")
    void usesTheConfiguredInitialStock(int initialStock) {
        contextRunner.withPropertyValues("reservation.initial-stock=" + initialStock).run(context -> {
            assertThat(context).hasNotFailed();
            assertExactStock(context.getBean(ReserveStock.class), initialStock);
        });
    }

    @ParameterizedTest(name = "reservation.initial-stock={0}")
    @ValueSource(strings = {"-1", "dez"})
    @DisplayName("estoque-inicial-configuravel/TI-03 — CA-03: valor negativo ou não inteiro impede a inicialização")
    void rejectsInvalidInitialStockAtStartup(String initialStock) {
        contextRunner.withPropertyValues("reservation.initial-stock=" + initialStock)
                .run(context -> assertThat(context).hasFailed());
    }

    private static void assertExactStock(ReserveStock service, int expected) {
        if (expected > 0) {
            assertThat(service.reserve("all", SKU, expected).reservation().quantity()).isEqualTo(expected);
        }
        ReservationRejected beyond = assertThrows(ReservationRejected.class, () -> service.reserve("beyond", SKU, 1));
        assertThat(beyond.reason()).isEqualTo(INSUFFICIENT_STOCK);
    }
}
