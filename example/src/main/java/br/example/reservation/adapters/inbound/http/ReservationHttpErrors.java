package br.example.reservation.adapters.inbound.http;

import br.example.reservation.core.domain.ReservationRejected;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice(assignableTypes = ReservationController.class)
class ReservationHttpErrors {

    private static final Logger LOG = LoggerFactory.getLogger(ReservationHttpErrors.class);

    @ExceptionHandler({ReservationHttpRequest.InvalidRequest.class, HttpMessageNotReadableException.class})
    ResponseEntity<ApiError> invalidRequest() {
        return reject(HttpStatus.BAD_REQUEST, "INVALID_REQUEST");
    }

    @ExceptionHandler(ReservationRejected.class)
    ResponseEntity<ApiError> rejected(ReservationRejected exception) {
        return switch (exception.reason()) {
            case SKU_NOT_FOUND -> reject(HttpStatus.NOT_FOUND, "SKU_NOT_FOUND");
            case KEY_REUSED -> reject(HttpStatus.CONFLICT, "KEY_REUSED");
            case INSUFFICIENT_STOCK -> reject(HttpStatus.CONFLICT, "INSUFFICIENT_STOCK");
        };
    }

    private static ResponseEntity<ApiError> reject(HttpStatus status, String code) {
        LOG.warn("Reservation rejected: {}", code);
        return ResponseEntity.status(status).body(new ApiError(code));
    }

    private record ApiError(String code) {
    }
}
